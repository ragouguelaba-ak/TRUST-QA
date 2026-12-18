package qa.course.entity;

import jakarta.persistence.*;

import jakarta.validation.constraints.Min;
import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.NotNull;
import jakarta.validation.constraints.Size;

import org.hibernate.annotations.CreationTimestamp;
import org.hibernate.annotations.UpdateTimestamp;

import qa.course.enums.CourseStatus;

import java.time.Instant;
import java.util.UUID;

@Entity
@Table(
        name = "courses",
        uniqueConstraints = {
                @UniqueConstraint(
                        name = "uk_courses_code",
                        columnNames = "code"
                )
        }
)
public class Course {

    @Id
    @GeneratedValue(strategy = GenerationType.UUID)
    private UUID id;

    @NotBlank
    @Size(max = 50)
    @Column(
            name = "code",
            nullable = false,
            length = 50
    )
    private String code;

    @NotBlank
    @Size(max = 200)
    @Column(
            name = "title",
            nullable = false,
            length = 200
    )
    private String title;

    @Size(max = 2000)
    @Column(
            name = "description",
            length = 2000
    )
    private String description;

    @NotNull
    @Min(1)
    @Column(
            name = "duration_minutes",
            nullable = false
    )
    private Integer durationMinutes;

    @NotNull
    @Enumerated(EnumType.STRING)
    @Column(
            name = "status",
            nullable = false,
            length = 20
    )
    private CourseStatus status = CourseStatus.DRAFT;

    @CreationTimestamp
    @Column(
            name = "created_at",
            nullable = false,
            updatable = false
    )
    private Instant createdAt;

    @UpdateTimestamp
    @Column(
            name = "updated_at",
            nullable = false
    )
    private Instant updatedAt;

    @Version
    @Column(name = "version")
    private Long version;

    // Required by JPA
    protected Course() {
    }

    // Business constructor
    public Course(
            String code,
            String title,
            String description,
            Integer durationMinutes
    ) {

        this.code = code;
        this.title = title;
        this.description = description;
        this.durationMinutes = durationMinutes;
    }

    // Getters

    public UUID getId() {
        return id;
    }

    public String getCode() {
        return code;
    }

    public String getTitle() {
        return title;
    }

    public String getDescription() {
        return description;
    }

    public Integer getDurationMinutes() {
        return durationMinutes;
    }

    public CourseStatus getStatus() {
        return status;
    }

    public Instant getCreatedAt() {
        return createdAt;
    }

    public Instant getUpdatedAt() {
        return updatedAt;
    }

    public Long getVersion() {
        return version;
    }

    // Setters

    public void setCode(String code) {
        this.code = code;
    }

    public void setTitle(String title) {
        this.title = title;
    }

    public void setDescription(String description) {
        this.description = description;
    }

    public void setDurationMinutes(Integer durationMinutes) {
        this.durationMinutes = durationMinutes;
    }

    public void setStatus(CourseStatus status) {
        this.status = status;
    }
}